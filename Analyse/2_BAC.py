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
# ANALYSE DES RÉSULTATS DU BACCALAURÉAT — Sessions 2024 et 2025
# Académies de Lille et Amiens (source : analyse_resultats_bac.sql)
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Le nombre d'inscrits a-t-il augmenté ou diminué ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Additionne les inscrits par session (CTE nb_inscrits), puis compare chaque
# session à la précédente avec LAG : différence absolue et évolution en %.
q1_evolution_inscrits = """
WITH nb_inscrits AS (
    SELECT
        session,
        SUM(nb_inscrits) AS nombre_inscrits
    FROM resultats_bac rb
    GROUP BY session
),
comparaison_inscrits AS (
    SELECT
        nombre_inscrits,
        session,
        LAG(nombre_inscrits) OVER (ORDER BY session) AS inscrits_precedents
    FROM nb_inscrits
)
SELECT
    session,
    nombre_inscrits,
    inscrits_precedents,
    nombre_inscrits - inscrits_precedents AS difference,
    ROUND(
        (nombre_inscrits - inscrits_precedents) * 100.0
        / NULLIF(inscrits_precedents, 0),
        2
    ) AS evolution
FROM comparaison_inscrits
ORDER BY session;
"""
# RÉSULTAT ET EXPLICATION :
# Entre 2024 et 2025, le nombre d'inscrits au
# baccalauréat dans les académies de Lille et Amiens
# est passé de 67 834 à 67 481.
# Cela représente une diminution de 353 inscrits,
# soit une baisse de 0,52 %.

# ------------------------------------------------------------------------------
# 2. Évolution du taux de réussite entre 2024 et 2025
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite par session (admis / présents), puis l'écart en
# points avec la session précédente (LAG).
q2_evolution_reussite = """
WITH reussite_par_annee AS (
    SELECT
        session,
        SUM(rb.nb_admis_totaux) * 100.0
        / NULLIF(SUM(rb.nb_presents), 0) AS taux_reussite
    FROM resultats_bac rb
    GROUP BY session
),
comparaison_reussite AS (
    SELECT
        session,
        taux_reussite,
        LAG(taux_reussite) OVER (ORDER BY session) AS taux_precedent
    FROM reussite_par_annee
)
SELECT
    session,
    ROUND(taux_reussite, 2) AS taux_reussite,
    ROUND(taux_precedent, 2) AS taux_precedent,
    ROUND(taux_reussite - taux_precedent, 2) AS difference_points
FROM comparaison_reussite
ORDER BY session;
"""
# RÉSULTAT ET EXPLICATION :
# Entre 2024 et 2025, le taux de réussite au
# baccalauréat dans les académies de Lille et Amiens
# est passé de 90,13 % à 90,47 %.
# Cela représente une légère hausse de 0,34 point
# de pourcentage.

# ------------------------------------------------------------------------------
# 3. Évolution du taux d'absentéisme
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux d'absentéisme par session ((inscrits − présents) /
# inscrits), puis l'écart en points avec la session précédente (LAG).
q3_evolution_absenteisme = """
WITH absenteisme AS (
    SELECT
        session,
        SUM(rb.nb_inscrits - nb_presents) * 100.0
        / NULLIF(SUM(nb_inscrits), 0) AS taux_absenteisme
    FROM resultats_bac rb
    GROUP BY session
),
comparaison_absenteisme AS (
    SELECT
        session,
        taux_absenteisme,
        LAG(taux_absenteisme) OVER (ORDER BY session) AS taux_precedent
    FROM absenteisme
)
SELECT
    session,
    ROUND(taux_absenteisme, 2) AS taux_absenteisme,
    ROUND(taux_precedent, 2) AS taux_precedent,
    ROUND(taux_absenteisme - taux_precedent, 2) AS difference_points
FROM comparaison_absenteisme
ORDER BY session;
"""
# RÉSULTAT ET EXPLICATION :
# Entre 2024 et 2025, le taux d'absentéisme
# dans les académies de Lille et Amiens
# reste quasiment stable, autour de 0,59 %.
# L'évolution est négligeable.

# ------------------------------------------------------------------------------
# 4 & 5. Quelle voie a connu la plus forte progression / la plus forte baisse ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite (admis / présents) par voie et par session,
# compare 2025 à 2024 avec LAG partitionné par voie, puis trie par progression
# décroissante : la première ligne est la plus forte progression, la dernière
# la plus faible (ou la plus forte baisse).
q4_5_evolution_par_voie = """
WITH reussite_par_annee AS (
    SELECT
        session,
        voie,
        SUM(rb.nb_admis_totaux) * 100.0
        / NULLIF(SUM(rb.nb_presents), 0) AS taux_reussite
    FROM resultats_bac rb
    GROUP BY session, voie
),
comparaison_reussite AS (
    SELECT
        session,
        voie,
        taux_reussite,
        LAG(taux_reussite) OVER (
            PARTITION BY voie
            ORDER BY session
        ) AS taux_precedent
    FROM reussite_par_annee
)
SELECT
    session,
    voie,
    ROUND(taux_reussite, 2) AS taux_reussite,
    ROUND(taux_precedent, 2) AS taux_precedent,
    ROUND(taux_reussite - taux_precedent, 2) AS difference_points
FROM comparaison_reussite
WHERE session = 2025
ORDER BY difference_points DESC;
"""
# RÉSULTAT ET EXPLICATION :
# La voie technologique connaît la plus forte
# progression du taux de réussite entre 2024 et 2025,
# avec une augmentation de 0,70 point de pourcentage.
#
# 5. Quelle voie a connu la plus forte baisse ?
# Aucune voie ne connaît de baisse du taux de réussite.
# La voie professionnelle présente cependant
# la progression la plus faible, avec +0,22 point.

# ------------------------------------------------------------------------------
# 6. Quel est l'écart entre les filles et les garçons ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite des filles et celui des garçons par session
# (CASE WHEN sur le sexe), puis leur écart en points.
q6_ecart_sexe = """
WITH reussite_par_sexe AS (
    SELECT
        session,
        rb.sexe,
        SUM(rb.nb_admis_totaux) * 100.0
        / NULLIF(SUM(rb.nb_presents), 0) AS taux_reussite
    FROM resultats_bac rb
    GROUP BY session, rb.sexe
),
comparaison_sexe AS (
    SELECT
        session,
        MAX(CASE WHEN sexe = 'Féminin' THEN taux_reussite END) AS taux_filles,
        MAX(CASE WHEN sexe = 'Masculin' THEN taux_reussite END) AS taux_garcons
    FROM reussite_par_sexe
    GROUP BY session
)
SELECT
    session,
    ROUND(taux_filles, 2) AS taux_filles,
    ROUND(taux_garcons, 2) AS taux_garcons,
    ROUND(taux_filles - taux_garcons, 2) AS ecarts_points
FROM comparaison_sexe
ORDER BY session;
"""
# RÉSULTAT ET EXPLICATION :
# Dans les académies de Lille et Amiens,
# les filles présentent un taux de réussite supérieur
# à celui des garçons en 2024 et en 2025.
# L'écart passe de 4,17 à 4,38 points de pourcentage.
# Malgré une amélioration des résultats pour les deux
# sexes, l'écart se creuse légèrement.

# ------------------------------------------------------------------------------
# 6.b Écart entre les filles et les garçons par académie et par session
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Même calcul que la question 6, détaillé par académie et par session.
q6b_ecart_sexe_academie = """
WITH reussite_par_sexe AS (
    SELECT
        session,
        libelle_academie,
        rb.sexe,
        SUM(rb.nb_admis_totaux) * 100.0
        / NULLIF(SUM(rb.nb_presents), 0) AS taux_reussite
    FROM resultats_bac rb
    GROUP BY session, libelle_academie, rb.sexe
),
comparaison_sexe AS (
    SELECT
        session,
        libelle_academie,
        MAX(CASE WHEN sexe = 'Féminin' THEN taux_reussite END) AS taux_filles,
        MAX(CASE WHEN sexe = 'Masculin' THEN taux_reussite END) AS taux_garcons
    FROM reussite_par_sexe
    GROUP BY session, libelle_academie
)
SELECT
    session,
    libelle_academie,
    ROUND(taux_filles, 2) AS taux_filles,
    ROUND(taux_garcons, 2) AS taux_garcons,
    ROUND(taux_filles - taux_garcons, 2) AS ecart_points
FROM comparaison_sexe
ORDER BY session, libelle_academie;
"""
# RÉSULTAT ET EXPLICATION :
# Dans les deux académies, les filles présentent
# un taux de réussite supérieur à celui des garçons.
#
# À Amiens, l'écart se réduit entre 2024 et 2025,
# passant de 5,52 à 5,10 points.
#
# À Lille, l'écart augmente, passant de
# 3,57 à 4,08 points.
#
# L'académie d'Amiens présente l'écart le plus
# important entre les filles et les garçons.

# ------------------------------------------------------------------------------
# 7. Quelles séries ou spécialités ont le plus progressé ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Harmonise d'abord les libellés de séries entre 2024 et 2025 (CASE : par
# exemple 'GENERALE' devient 'BAC GENERAL'), puis calcule le taux de réussite
# par série et session et la progression en points entre 2024 et 2025 (LAG),
# triée de la plus forte à la plus faible.
q7_progression_series = """
WITH harmonisation_series AS (
    SELECT
        *,
        CASE
            WHEN serie = 'GENERALE' THEN 'BAC GENERAL'
            WHEN serie = 'ST2S' THEN 'BAC ST2S'
            WHEN serie = 'STAV' THEN 'BAC STAV'
            WHEN serie = 'STD2A' THEN 'BAC STD2A'
            WHEN serie = 'STHR' THEN 'BAC STHR'
            WHEN serie = 'STI2D' THEN 'BAC STI2D'
            WHEN serie = 'STL' THEN 'BAC STL'
            WHEN serie = 'STMG' THEN 'BAC STMG'
            ELSE serie
        END AS serie_harmonisee
    FROM resultats_bac
),
reussite_par_serie AS (
    SELECT
        session,
        serie_harmonisee,
        SUM(rb.nb_admis_totaux) * 100.0
        / NULLIF(SUM(rb.nb_presents), 0) AS taux_reussite
    FROM harmonisation_series rb
    GROUP BY session, serie_harmonisee
),
comparaison_reussite AS (
    SELECT
        session,
        serie_harmonisee,
        taux_reussite,
        LAG(taux_reussite) OVER (
            PARTITION BY serie_harmonisee
            ORDER BY session
        ) AS taux_precedent
    FROM reussite_par_serie
)
SELECT
    session,
    serie_harmonisee,
    ROUND(taux_reussite, 2) AS taux_reussite,
    ROUND(taux_precedent, 2) AS taux_precedent,
    ROUND(taux_reussite - taux_precedent, 2) AS difference_points
FROM comparaison_reussite
WHERE session = 2025
ORDER BY difference_points DESC NULLS LAST;
"""
# RÉSULTAT ET EXPLICATION :
# Entre 2024 et 2025, le BAC STHR enregistre
# la plus forte progression du taux de réussite,
# passant de 92,41 % à 98,45 %, soit +6,04 points.
# Il est suivi du BAC STL (+2,15 points)
# et du BAC STI2D (+2,01 points).
# Le BAC STMG enregistre une légère baisse
# de 0,26 point.
#
# Une harmonisation des intitulés des séries
# a été nécessaire pour comparer les deux années.
# Les séries professionnelles ne sont pas encore
# comparables en raison des différences de libellés.

# 02/12/2026
# ==============================================================================
# ANALYSE SELON LE STATUT DES CANDIDATS (2024-2025)
# ==============================================================================

# ------------------------------------------------------------------------------
# Statut 1. Quels sont les statuts de candidats les plus représentés ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Additionne les inscrits par statut de candidat (scolaire, apprentissage,
# formation continue...) et les trie du plus au moins représenté.
statut_q1_inscrits = """
SELECT
    rb.statut_candidat,
    SUM(nb_inscrits) AS total_inscrits
FROM resultats_bac rb
GROUP BY rb.statut_candidat
ORDER BY total_inscrits DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Conclusion :
# Le statut scolaire est le plus représenté avec
# 127 496 inscrits, suivi de l'apprentissage avec
# 5 688 inscrits.
# La formation continue est le statut le moins
# représenté avec seulement 187 inscrits.
# Les candidats préparant leur baccalauréat dans
# le cadre d'une scolarité classique sont donc
# largement majoritaires sur les deux années étudiées.

# ------------------------------------------------------------------------------
# Statut 2. Quel statut présente le meilleur taux de réussite ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite (admis / présents) par statut de candidat, du
# plus élevé au plus faible.
statut_q2_reussite = """
SELECT
    statut_candidat,
    ROUND(SUM(nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY rb.statut_candidat
ORDER BY taux_reussite DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Conclusion :
# Le statut scolaire présente le meilleur taux de
# réussite avec 90,91 %, suivi de la formation
# continue avec 86,63 % et de l'apprentissage
# avec 84,28 %.
# Les candidats individuels présentent le taux
# de réussite le plus faible avec 52,10 %.
# L'écart entre ces deux statuts est de 38,81
# points de pourcentage.
# Ces résultats doivent être nuancés en raison
# des différences d'effectifs entre les statuts.

# ------------------------------------------------------------------------------
# Statut 3. Quel statut présente le plus fort taux d'échec ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux d'échec (refusés / présents) par statut de candidat, du plus
# élevé au plus faible.
statut_q3_echec = """
SELECT
    rb.statut_candidat,
    ROUND(SUM(rb.nb_refuses_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_echec
FROM resultats_bac rb
GROUP BY rb.statut_candidat
ORDER BY taux_echec DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Les candidats individuels présentent le taux
# d'échec le plus élevé avec 47,90 %, suivis des
# candidats en enseignement à distance avec 29,90 %.
# À l'inverse, les candidats scolaires présentent
# le taux d'échec le plus faible avec 9,09 %.
# L'écart entre ces deux statuts est de 38,81
# points de pourcentage.

# ------------------------------------------------------------------------------
# Statut 4. Quel statut présente le plus fort taux d'absentéisme ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux d'absentéisme ((inscrits − présents) / inscrits) par statut
# de candidat, du plus élevé au plus faible.
statut_q4_absenteisme = """
SELECT
    rb.statut_candidat,
    ROUND((SUM(nb_inscrits) - SUM(nb_presents)) * 100.0 / NULLIF(SUM(nb_inscrits), 0), 2) AS taux_absent
FROM resultats_bac rb
GROUP BY rb.statut_candidat
ORDER BY taux_absent DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Les candidats individuels présentent le taux
# d'absentéisme le plus élevé avec 36,99 %.
# Ils sont suivis par les candidats en formation
# continue avec 8,02 %.
# Les candidats scolaires présentent le taux
# d'absentéisme le plus faible avec 0,07 %.
# Ces résultats montrent des écarts importants
# entre les différents statuts de candidats.

# ------------------------------------------------------------------------------
# Statut 5. Les écarts de réussite entre les statuts varient-ils selon la voie ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite par statut de candidat et par voie, pour voir si
# les écarts entre statuts changent selon la voie.
statut_q5_reussite_par_voie = """
SELECT
    statut_candidat,
    voie,
    ROUND(SUM(rb.nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY rb.statut_candidat, rb.voie
ORDER BY rb.voie, taux_reussite DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Conclusion :
# Les écarts de réussite entre les statuts varient
# selon la voie du baccalauréat.
# Les candidats scolaires obtiennent les meilleurs
# résultats dans les voies générale (96,60 %)
# et technologique (90,20 %).
# Dans la voie professionnelle, la formation continue
# présente le meilleur taux de réussite (86,63 %).
# Les candidats individuels présentent les taux
# de réussite les plus faibles dans les trois voies.
# L'écart entre les candidats scolaires et individuels
# est moins important dans la voie professionnelle
# (29,36 points) que dans la voie générale (42,30 points)
# et technologique (42,83 points).
# Ces résultats restent à nuancer selon les effectifs.

# ------------------------------------------------------------------------------
# Statut 6.1 Comparaison des taux de réussite par statut et par année
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite par statut de candidat et par session (2024 et
# 2025), en vue de comparer les deux années.
statut_q6_1_reussite_annuelle = """
SELECT
    statut_candidat,
    session,
    ROUND(SUM(rb.nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY rb.statut_candidat, rb.session
ORDER BY rb.statut_candidat, rb.session ASC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultat : un taux de réussite par statut et par session (une ligne par couple).
# Explication : ces taux servent de base à la requête 6.2 ci-dessous, qui en
# calcule l'évolution chiffrée.

# ------------------------------------------------------------------------------
# Statut 6.2 Évolution des taux de réussite entre 2024 et 2025 en points de pourcentage
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Met les taux de réussite 2024 et 2025 côte à côte pour chaque statut
# (MAX(CASE WHEN session = ...)), puis calcule l'évolution en points de
# pourcentage, de la plus forte hausse à la plus forte baisse.
statut_q6_2_evolution_reussite = """
WITH taux_de_reussite_par_annee AS (
    SELECT
        statut_candidat,
        session,
        ROUND(SUM(rb.nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_reussite
    FROM resultats_bac rb
    GROUP BY rb.statut_candidat, rb.session
)
SELECT
    statut_candidat,
    MAX(CASE WHEN session = 2024 THEN taux_reussite END) AS taux_2024,
    MAX(CASE WHEN session = 2025 THEN taux_reussite END) AS taux_2025,
    MAX(CASE WHEN session = 2025 THEN taux_reussite END)
    - MAX(CASE WHEN session = 2024 THEN taux_reussite END) AS evolution
FROM taux_de_reussite_par_annee
GROUP BY statut_candidat
ORDER BY evolution DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Conclusion :
# Entre 2024 et 2025, quatre statuts sur cinq
# connaissent une progression du taux de réussite.
#
# La formation continue présente la plus forte
# progression avec +8,95 points de pourcentage,
# suivie des candidats individuels (+5,25 points)
# et des candidats en apprentissage (+3,66 points).
#
# Le statut scolaire reste relativement stable
# avec une progression de 0,20 point.
#
# L'enseignement à distance est le seul statut
# enregistrant une baisse (-5,60 points).
#
# Ces évolutions restent à nuancer selon les effectifs
# de chaque statut et de chaque année.

# ==============================================================================
# EXÉCUTION DES REQUÊTES
# ==============================================================================
# Les résultats sont mis en cache 1 h dans .cache_snowflake/ (voir snowflake_client.py).
# Pour forcer une lecture fraîche : client.query(sql, refresh=True).
with client:
    df_q1_inscrits = client.query(q1_evolution_inscrits)
    df_q2_reussite = client.query(q2_evolution_reussite)
    df_q3_absenteisme = client.query(q3_evolution_absenteisme)
    df_q4_5_voie = client.query(q4_5_evolution_par_voie)
    df_q6_sexe = client.query(q6_ecart_sexe)
    df_q6b_sexe_acad = client.query(q6b_ecart_sexe_academie)
    df_q7_series = client.query(q7_progression_series)
    df_statut_q1 = client.query(statut_q1_inscrits)
    df_statut_q2 = client.query(statut_q2_reussite)
    df_statut_q3 = client.query(statut_q3_echec)
    df_statut_q4 = client.query(statut_q4_absenteisme)
    df_statut_q5 = client.query(statut_q5_reussite_par_voie)
    df_statut_q6_1 = client.query(statut_q6_1_reussite_annuelle)
    df_statut_q6_2 = client.query(statut_q6_2_evolution_reussite)

# ==============================================================================
# AFFICHAGE DES RÉSULTATS
# ==============================================================================
# resultats = [
#     ("1. Évolution du nombre d'inscrits", df_q1_inscrits),
#     ("2. Évolution du taux de réussite", df_q2_reussite),
#     ("3. Évolution du taux d'absentéisme", df_q3_absenteisme),
#     ("4 & 5. Évolution par voie (2024 -> 2025)", df_q4_5_voie),
#     ("6. Écart filles / garçons (global)", df_q6_sexe),
#     ("6.b Écart filles / garçons par académie", df_q6b_sexe_acad),
#     ("7. Progression par série harmonisée", df_q7_series),
#     ("Statut 1. Représentation des statuts", df_statut_q1),
#     ("Statut 2. Taux de réussite par statut", df_statut_q2),
#     ("Statut 3. Taux d'échec par statut", df_statut_q3),
#     ("Statut 4. Taux d'absentéisme par statut", df_statut_q4),
#     ("Statut 5. Taux de réussite par statut et voie", df_statut_q5),
#     ("Statut 6.1 Taux de réussite par statut et année", df_statut_q6_1),
#     ("Statut 6.2 Évolution du taux de réussite par statut", df_statut_q6_2),
# ]

# afficher_resultats(resultats)
